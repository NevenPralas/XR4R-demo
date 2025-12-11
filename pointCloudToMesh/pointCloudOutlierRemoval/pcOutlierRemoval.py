import open3d as o3d
import sys


def create_mesh_from_pointcloud(input_file, output_file="radiusOutlier.ply"):
    print("Load a ply point cloud, print it, and render it")
    pcd = o3d.io.read_point_cloud(input_file)
    o3d.visualization.draw_geometries([pcd],
                                      zoom=0.3412,
                                      front=[0.4257, -0.2125, -0.8795],
                                      lookat=[2.6172, 2.0475, 1.532],
                                      up=[-0.0694, -0.9768, 0.2024])

    #print("Downsample the point cloud with a voxel of 0.05")
    #voxel_down_pcd = pcd.voxel_down_sample(voxel_size=0.05)

    #o3d.visualization.draw_geometries([voxel_down_pc],
    #                                  zoom=0.3412,
    #                                  front=[0.4257, -0.2125, -0.8795],
    #                                  lookat=[2.6172, 2.0475, 1.532],
    #                                  up=[-0.0694, -0.9768, 0.2024])

    cl, ind = pcd.remove_radius_outlier(nb_points=16, radius=0.03)
    
    #print("Every 5th points are selected")
    #uni_down_pcd = pcd.uniform_down_sample(every_k_points=4)
    #o3d.visualization.draw_geometries([uni_down_pcd],
    #                                  zoom=0.3412,
    #                                  front=[0.4257, -0.2125, -0.8795],
    #                                  lookat=[2.6172, 2.0475, 1.532],
    #                                  up=[-0.0694, -0.9768, 0.2024])
    
    print("Saved successful")
    success = o3d.io.write_point_cloud(output_file, cl)
    
def display_inlier_outlier(input_file):
    cloud = o3d.io.read_point_cloud(input_file)
    ind = [0, 5, 8, 10]
    inlier_cloud = cloud.select_by_index(ind)
    outlier_cloud = cloud.select_by_index(ind, invert=True)
    
    print("Showing outliers (red) and inliers (gray): ")
    outlier_cloud.paint_uniform_color([1, 0, 0])
    inlier_cloud.paint_uniform_color([0.8, 0.8, 0.8])
    o3d.visualization.draw_geometries([inlier_cloud, outlier_cloud],
                                      zoom=0.3412,
                                      front=[0.4257, -0.2125, -0.8795],
                                      lookat=[2.6172, 2.0475, 1.532],
                                      up=[-0.0694, -0.9768, 0.2024])
    
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python pcOutlierRemovalDoc.py path/to/input.ply [output.ply]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "radiusOutlier.ply"
    
    create_mesh_from_pointcloud(input_file, output_file)
    #cloud = sys.argv[1]

    #display_inlier_outlier(cloud)